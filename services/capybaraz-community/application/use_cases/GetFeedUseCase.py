from dataclasses import dataclass
from typing import Union

from domain.entities.Announcement import Announcement
from domain.entities.Post import Post
from domain.ports.IAnnouncementRepository import IAnnouncementRepository
from domain.ports.IPostRepository import IPostRepository


@dataclass
class FeedPage:
    items: list[Union[Post, Announcement]]
    next_cursor: str | None
    has_more: bool


class GetFeedUseCase:
    """Cursor-paginated scored feed with announcement injection (1 per 10 items)."""

    def __init__(
        self,
        post_repo: IPostRepository,
        announcement_repo: IAnnouncementRepository,
    ) -> None:
        self._post_repo = post_repo
        self._announcement_repo = announcement_repo

    async def execute(self, cursor: str | None = None, limit: int = 20) -> FeedPage:
        posts, next_cursor = await self._post_repo.get_feed_page(cursor, limit)

        if not posts:
            return FeedPage(items=[], next_cursor=next_cursor, has_more=next_cursor is not None)

        sample_size = max(1, len(posts) // 10)
        announcements = await self._announcement_repo.list_active_sample(sample_size)

        items: list[Union[Post, Announcement]] = list(posts)
        for i, announcement in enumerate(announcements):
            insert_pos = (i + 1) * 10 - 1
            if insert_pos < len(items):
                items.insert(insert_pos, announcement)
            else:
                items.append(announcement)

        return FeedPage(items=items, next_cursor=next_cursor, has_more=next_cursor is not None)
